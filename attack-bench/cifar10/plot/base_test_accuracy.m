x = 10:10:200;
my = [32.58, 37.27, 40.30, 43.26, 44.32, 45.53, 46.78, 48.11, 49.11, 49.68, 50.76, 52.01, 52.41, 52.62, 53.54, 53.73, 54.80, 54.72, 55.72, 55.50];
my=my/100;
krum = [32.74, 34.95, 37.79, 42.19, 43.88, 45.81, 46.78, 47.74, 48.89, 49.35, 49.78, 50.58, 50.92, 51.74, 51.75, 52.21, 53.00, 53.54, 54.11, 53.44];
krum = krum /100;

user = [21.23, 28.76, 31.95, 34.27, 35.21, 35.90, 36.80, 38.82, 39.78, 40.63, 42.05, 42.43, 43.06, 43.48, 44.15, 44.53, 45.22, 45.38, 45.94, 46.64];
user = user/100;

avg = [21.37, 27.96, 30.80, 33.48, 34.65, 35.28, 36.41, 38.31, 39.68, 40.89, 41.91, 42.49, 42.84, 43.61, 44.16, 44.63, 44.93, 44.68, 45.19, 45.73];
avg = avg/100;

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg

% mc = [62, 107, 7] / 255;
% kc = [237, 177, 32] / 255;
% uc = [126, 47, 142] / 255;
% ac = [217, 83, 25] / 255;

% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'FedAegis');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'southeast', 'FontWeight', 'bold');

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.25, 0.6]); % Set the Y-axis limits.
yticks(0.25:0.05:0.55); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/cifar10_base_test_accuracy.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
