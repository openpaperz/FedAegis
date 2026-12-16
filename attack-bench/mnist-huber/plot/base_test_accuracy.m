x = 10:10:200;
my = [8.85, 9.05, 12.16, 16.05, 22.76, 27.91, 33.00, 37.45, 38.03, 41.85, 42.02, 44.34, 47.53, 48.64, 51.71, 54.33, 54.12, 54.47, 54.86, 56.10];
my = my/100;
krum = [9.77, 8.74, 8.22, 8.25, 8.98, 8.48, 9.30, 9.91, 9.90, 10.01, 9.85, 9.64, 10.60, 8.92, 10.56, 10.11, 10.52, 9.72, 10.01, 10.24];
krum = krum/100;
user = [9.66, 7.44, 6.98, 6.23, 7.87, 8.04, 9.07, 9.78, 9.60, 9.26, 8.67, 8.59, 8.26, 7.99, 8.58, 8.33, 8.27, 8.00, 8.10, 7.63];
user = user/100;
avg = [9.63, 7.99, 7.47, 7.03, 7.69, 8.17, 8.57, 9.08, 9.21, 8.80, 8.03, 8.16, 8.30, 8.02, 8.52, 8.56, 8.60, 8.23, 8.09, 7.58];
avg = avg/100;

dp = [10.32, 12.93, 15.85, 10.60, 9.45, 10.13, 9.71, 9.03, 9.78, 11.61, 10.83, 10.41, 11.48, 11.99, 11.85, 10.81, 11.47, 12.23, 11.40, 11.89];
dp = dp/100;

colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;
77   77   77;];
colors = colors/255;
mc = colors(4, :); % myagg
kc = colors(3, :); % krum
uc = colors(2, :); % udp
ac = colors(1, :); % avg
dpc = colors(5, :); % dp-brem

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
plot(x, dp, '-', 'Marker', 'd', 'Color', dpc, 'LineWidth', 1.5, 'DisplayName', 'DP-BREM');

legend('Location', 'east', 'FontWeight', 'bold');

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([10, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.05, 0.60]); % Set the Y-axis limits.
yticks(0.1:0.1:0.6); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/mnist_huber_base_test_accuracy.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
