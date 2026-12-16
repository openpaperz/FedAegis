x = 10:10:200;
my = [24.56, 32.53, 34.06, 40.11, 40.14, 42.21, 40.09, 39.39, 42.22, 43.17, 45.24, 32.81, 41.66, 44.11, 44.94, 42.16, 38.09, 42.74, 43.93, 43.16];
my=my/100;
krum = [9.50, 33.41, 27.14, 34.87, 40.40, 32.84, 28.18, 18.47, 23.99, 29.47, 30.17, 26.89, 29.78, 18.57, 25.77, 18.90, 21.73, 28.77, 24.31, 17.77];
krum = krum /100;

user = [0.00, 4.68, 11.13, 19.67, 19.19, 14.27, 16.10, 13.53, 8.71, 5.86, 11.74, 6.27, 6.59, 4.67, 4.47, 4.80, 3.82, 3.08, 3.47, 3.98];
user = user/100;

avg = [0.00, 1.49, 6.36, 14.48, 14.03, 11.20, 14.93, 14.16, 9.98, 5.84, 9.88, 5.10, 5.08, 3.64, 3.57, 3.68, 3.21, 2.82, 3.27, 3.60];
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

legend('Location', 'northwest', 'FontWeight', 'bold');

set(gca, 'FontSize', 28, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.0, 0.7]); % Set the Y-axis limits.
yticks(0.0:0.1:0.5); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/mnist_backdoor_test_accuracy.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
